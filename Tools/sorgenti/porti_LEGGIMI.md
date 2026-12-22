# Riva, porti e mura: fonti e stime

Dati in `porti.json` e `terrapieni.json`, letti da `Tools/porti.py`, `Tools/terrapieni.py` e `Tools/genera_rilievo.py`.

**Fonti**
- Linea di costa, moli, pontili, mura, fanali: © OpenStreetMap contributors (ODbL), dai file di `Tools/osm_cache/`.
- Tipo di riva, posto delle barche, pontili mancanti: ortofoto 2023 del SIT Puglia (Regione Puglia), solo guardata: nel progetto non c'è.
- Case, altezze e quote a terra: DBT della Regione Puglia (cache in `Tools/dbt_cache/`).

**Stime e scelte**
- Modello, verso, misura e riempimento delle barche sono sorteggiati (sempre uguali) attorno ai valori letti sulla foto.
- Pontiletti aggiunti per avere un posto barca libero dove c'è il luogo "porto" delle missioni: Otranto, attorno a (616, 215);
  Porto Cesareo, attorno a (-306, -358). Nella realtà non ci sono.
- Gallipoli, castello: sta al livello delle banchine (1,6 m), come nel suo modello; per questo la strada davanti al mercato
  scende fino a lì, più che nella realtà.
- Gallipoli, rampa della spiaggia della Purità: posizione dalla foto, larghezza (4,8 m) e pendenza stimate.
- Mura: altezza dalle quote del DBT; scarpa, cordone e parapetto (1 m) uguali lungo tutto il giro.
- Approdo della Zinzulusa: moletto e gozzi inventati.
