# Roadmap

## Fatto (questa prima versione)

- [x] Base SanAndreasUnity importata (MIT), submodule collegati.
- [x] Mappa del Salento generata da dati (`world.json`): costa, mare, 20 paesi, 15 strade, 32 luoghi.
- [x] Paesi procedurali "salentini": case a corte bianche, terrazze, centro storico fitto, periferia rada.
- [x] Monumenti segnaposto: chiese/basiliche in pietra leccese, Cappella di San Paolo, Guglia di Soleto, castelli, faro di Leuca, porti, stazione, masseria, cava, pineta, Quercia Vallonea, Porta Napoli.
- [x] Campagna: uliveti (con zone colpite dalla Xylella), muretti a secco, pajare.
- [x] NavMesh dinamica attorno al giocatore (per l'IA).
- [x] Sistema missioni data-driven + HUD + salvataggio + diario.
- [x] Storia completa in 13 missioni.
- [x] Strumenti: validatore, anteprima mappa, import da OpenStreetMap.

## Da fare — in ordine di priorità

1. **Primo test in Unity.** Il codice è stato scritto e controllato a mano ma **non ancora compilato in Unity**:
   aprire il progetto, sistemare eventuali errori di compilazione, provare la missione 1.
2. ~~**Paesi veri**~~ — fatto per tutti i 20 paesi: vie, piazze, edifici e costa da OSM, monumenti alle coordinate reali,
   ~1.500 locali con nome storpiato. Restano: **modelli 3D** dei monumenti (vedi MODELLI.md) e la revisione a mano dei nomi automatici.
3. ~~**Costa più precisa**~~ — fatto: 1.273 punti da OSM (`Tools/costa_osm.py`), allineata alla costa vera dei paesi di mare.
4. ~~**Traffico e pedoni**~~ — fatto: auto guidate dall'IA sulla rete stradale vera (Traffic.cs, RoadNetwork.cs) e pedoni sui
   marciapiedi (Pedestrians.cs). Da migliorare: sensi unici, semafori/precedenze, pedoni che attraversano.
5. ~~**Minimappa**~~ — fatto: SalentoMinimap.cs + Tools/genera_minimappa.py (mappa grande con Tab).
6. **Asset propri** (il passo grosso): personaggi, auto (Ape Piaggio, Panda, Fiat Uno, Vespa), armi, suoni e animazioni originali,
   per non dipendere dai file di GTA San Andreas e poter pubblicare il gioco.
7. **Acqua vera** (nuotare, barche) per missioni in mare (contrabbando, Grotta Zinzulusa).
8. **Audio**: dialoghi doppiati in dialetto, radio con musica salentina con licenza.
9. **Nome del progetto**: per una pubblicazione evitare marchi registrati (es. "GTA") nel nome.
