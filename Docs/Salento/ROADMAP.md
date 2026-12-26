# Roadmap: a che punto siamo

Aggiornata il 26/12/2026. È la pagina corta: che cosa c'è, che cosa viene adesso, che cosa viene dopo.
I dettagli sono in [COSA_CE.md](COSA_CE.md) (quello che c'è) e in [DA_FARE.md](DA_FARE.md) (quello che manca, voce per voce).

## Oggi nel gioco

| | Quanto |
|---|---|
| Paesi con vie e case vere | 32 |
| Missioni | 63: 24 della storia in 5 atti, 39 secondarie |
| Veicoli | 75, tutti con un modello vero |
| Locali col nome storpiato | circa 2.900 (469 con l'insegna disegnata) |
| Monumenti e luoghi modellati sul vero | 191 |
| Stazioni del treno | 21, su 111 km di binario |
| Personaggi | 98 in `personaggi.json`; tutti quelli delle missioni hanno un corpo loro |

Il gioco non usa file di altri giochi: è partito da SanAndreasUnity e ora ha un nucleo tutto suo.

## Le tappe fatte

- [x] **Prima versione**: base presa da SanAndreasUnity (MIT), mappa generata dai dati, 20 paesi, 13 missioni.
- [x] **Paesi veri**: vie, piazze, case e costa da OpenStreetMap; sagome e altezze dalle carte della Regione Puglia; rilievo vero.
- [x] **Nucleo nostro**: personaggi, veicoli, guida, polizia e salvataggio nostri, senza file di GTA San Andreas.
- [x] **Traffico e gente**: auto sulle strade vere con semafori e precedenze, passanti, bagnanti, carabinieri.
- [x] **Mappe**: radar a tamburello, mappa grande col dettaglio che cresce, strada segnata fino all'obiettivo.
- [x] **Acqua**: si nuota, si guidano gozzi e motoscafi, porti con le barche.
- [x] **Treno, superstrade, ponti** e base aerea coi jet da rubare.
- [x] **Storia riscritta** (dicembre 2026): 24 missioni in 5 atti, con le scene come nei GTA.
- [x] **HUD, menu, diario, telefono**, ruote delle armi e della radio.
- [x] **Attività**: sala scommesse con slot e cavalli, briscola e patrunu al tavolo, officina, taglie, corse, consegne.
- [x] **Ultime entrate (25-26 dicembre 2026)**:
  - paesi nuovi: Squinzano, Frigole, San Pancrazio Salentino (con la vecchia pista dei bombardieri e i due bunker);
  - mappa allungata a nord fino a Casalabate, confine senza montagne finte, tre tratte di ferrovia in più;
  - attività: auto su commissione e cavallo di ritorno, tassista abusivo a Lecce, guerra dei parcheggi a Gallipoli;
  - gente: 19 modi di camminare, gesti nei dialoghi, passanti che chiacchierano, anziani con facce vere, sette corporature;
  - luoghi: una ventina di torri costiere, Castelforte con la guglia, il cementificio, dieci ville di Leuca, molte chiese;
  - la Gym, le stanze per provare una meccanica alla volta.

## Adesso

1. **Provare in Unity quello che è stato fatto dal cloud.** Quasi tutto il lavoro di dicembre è scritto e controllato fuori da Unity,
   ma non ancora giocato: paesi nuovi, attività nuove, modelli, Gym. La lista di che cosa guardare è in [DA_FARE.md](DA_FARE.md);
   come farsi costruire il gioco senza PC è in [PROVE_CLOUD.md](PROVE_CLOUD.md).
2. **Rapine ai negozi**, con la maschera o senza: l'ultima delle quattro attività scelte il 26/12/2026 ([ATTIVITA_IDEE.md](ATTIVITA_IDEE.md)).
3. **Paesi nuovi nelle zone vuote**: restano Calimera, Cellino San Marco, Presicce, Ruffano e Borgagne fra i primi, poi altri otto.
4. **Modelli**: le altre 32 torri costiere e i monumenti dei paesi nuovi ([MODELLI_ELENCO.md](MODELLI_ELENCO.md)).

## Dopo

- **Voci**: il doppiaggio in dialetto. Il copione c'è ([COPIONE_DOPPIAGGIO.md](COPIONE_DOPPIAGGIO.md)), le registrazioni no.
- **Musica e suoni**: brani per le radio, con licenza o composti apposta; motori, campane, mare e cicale veri al posto di quelli fatti dal gioco.
- **Fluidità e memoria**, soprattutto a Lecce; poi i comandi a schermo per giocare dal cellulare, per ora rimandati.
- **Primi dieci minuti** che insegnano a giocare, salvataggio automatico, punti di ripresa a metà missione.
- **Eseguibile da distribuire**: oggi il gioco si prova aprendo il progetto in Unity.
