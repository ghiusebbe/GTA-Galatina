# Riva, porti e mura: fonti e stime

Dati in `porti.json` e `terrapieni.json`, letti da `Tools/porti.py`, `Tools/terrapieni.py` e `Tools/genera_rilievo.py`.

**Fonti**
- Linea di costa, moli, pontili, mura, fanali: © OpenStreetMap contributors (ODbL), dai file di `Tools/osm_cache/`.
- Tipo di riva, posto delle barche, pontili mancanti: ortofoto 2023 del SIT Puglia (Regione Puglia), solo guardata: nel progetto non c'è.
- Case, altezze e quote a terra: DBT della Regione Puglia (cache in `Tools/dbt_cache/`).
- Otranto, quote del fossato, delle piazze e delle strade attorno: punti quotati della Carta Tecnica Regionale 2008 (SIT Puglia).

**Stime e scelte**
- San Cataldo: attorno alla punta del Molo di Adriano la riva è spiaggia (ortofoto 2016 e 2023), non scoglio.
- Modello, verso, misura e riempimento delle barche sono sorteggiati (sempre uguali) attorno ai valori letti sulla foto.
- Pontiletti aggiunti per avere un posto barca libero dove c'è il luogo "porto" delle missioni: Otranto, attorno a (616, 215);
  Porto Cesareo, attorno a (-306, -358). Nella realtà non ci sono.
- Gallipoli, castello: sta al livello delle banchine (1,6 m), come nel suo modello; per questo la strada davanti al mercato
  scende fino a lì, più che nella realtà.
- Gallipoli, ristorante sull'acqua: OpenStreetMap disegna come terra anche il pontile. Qui la costa è tagliata (`stacca`) e resta solo lo
  scoglio a nord-ovest; le barche del ventaglio (`ormeggiate`) sono messe una a una dalle foto aeree 2019 e 2023, tipo stimato.
- Gallipoli, rampa della spiaggia della Purità: posizione dalla foto, larghezza (4,8 m) e pendenza stimate.
- Otranto: numero e forma degli archi dei due ponti, altezza di Porta Terra e delle due metà di Torre Alfonsina, scala del
  lungomare (2,4 m) stimati. Torre Matta è alta come nel DBT (17,8 m), ma senza cannoniere.
- Otranto, bastione sul porto: nel DBT le case partono dalla banchina; qui l'altezza è contata dalla strada in cima al muro.
- Mura: altezza dalle quote del DBT; scarpa, cordone e parapetto (1 m) uguali lungo tutto il giro.
- San Foca, Santa Caterina, Torre Colimena: moli, pontili e posti barca da OpenStreetMap e dall'ortofoto 2023. A Torre Colimena parte
  del moletto è stimata. Le barche da prendere stanno in un posto libero della banchina scelto a occhio.
- Leuca, acqua chiusa dentro il molo (`bacini`): contorno letto sull'ortofoto 2023, perché in OpenStreetMap è spostato di una decina di
  metri. Tipo di riva e piazzale di cemento (`piazzali`) dalla stessa foto; la profondità è quella solita del mare del gioco.
- Frigole: darsena, canale e fondo del bacino di Acquatina (`bacini`) letti sull'ortofoto 2023, perché OpenStreetMap li dà come un'acqua sola che
  passa sotto i ponti: qui l'acqua si ferma ai due ponti, che restano terra. Le sponde murate del canale sono `argini` (niente cemento attorno).
  Le file di barche a secco (`aSecco`) seguono quelle della foto; modello, misura e scarti di posto e di verso sono sorteggiati.
- Approdo della Zinzulusa: moletto e gozzi inventati.
