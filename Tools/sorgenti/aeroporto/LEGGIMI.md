# Aeroporto militare di Galatina: fonti

`pianta.json` è l'estratto dei dati veri; `python3 Tools/aeroporto.py` lo trasforma in `Resources/Salento/aeroporto.json`.
Metri veri dal punto lat 40.2392, lon 18.1333: x verso est, y verso nord.

- **Pianta**: OpenStreetMap (© contributori OSM, ODbL): recinto (way 86832643, 1544543130, 1544920002), pista 14/32, raccordi,
  piazzali, strade interne, edifici.
- **Altezze degli edifici**: DBT della Regione Puglia (© Regione Puglia – SIT Puglia). Dove manca l'altezza è stimata dal
  tipo di edificio.
- **Alberi**: dalle macchie verdi della foto aerea della Regione Puglia (SIT Puglia), una pianta ogni 7 m circa. La stessa foto è
  servita per controllare la pianta; non è nel progetto.

Stimati o inventati:

- **Cancello ovest**: nella realtà lì c'è una stradina ma la rete è chiusa. Serve al gioco, che vuole due vie d'entrata.
- **Seconda fila di ricoveri dei jet**: vista sulla foto aerea, in OSM non c'è; le misure sono quelle della prima fila.
- **Alzati** di hangar, torre di controllo, caserme e portale: forme tipiche, non rilevate da foto da terra.
- **Altane, torri faro, posti di guardia, radar, serbatoio a scacchi, cartelli, camion, jersey, monumento, jet sui piazzali**:
  messi da noi, in punti credibili.
- **Reparto e mezzi**: il 69° Stormo (scuola di volo), il suo stemma col dodo e il jet "Maccarruni M-33" sono inventati.
  Un 69° Stormo vero non risulta (cercato a dicembre 2026). Lo stemma lo fa `Tools/stemma_stormo.py`: `stemma_69.png` con la
  scritta, `stemma_69_piccolo.png` senza, per la coda dei jet e i cartelli.
  Niente nomi, stemmi o insegne di reparti veri.

La mimetica degli avieri è ridipinta da noi (`Tools/avieri_divisa.py`) sulla divisa dei carabinieri del gioco, che nasce dai
personaggi Microsoft Rocketbox (MIT).
