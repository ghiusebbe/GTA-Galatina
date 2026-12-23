# Basilica di San Pietro, Otranto: fonti

Chiesetta bizantina del IX-X secolo in cima alla città vecchia: croce greca dentro un quadrato, tamburo con cupola, tre absidi a est.
Ricetta: `Modelli/otranto_san_pietro.py`.

## Posizione
- Punto = centro del quadrato di OpenStreetMap (9,6 m per lato), che nelle ortofoto della Regione Puglia torna entro mezzo metro; `heading` 65,4.
- La `clearArea` toglie la sagoma della chiesa di OSM; le case attorno restano.

## Foto (solo riferimento: nessuna è nel progetto o sul modello; licenza non dichiarata, non ripubblicare)
| Che cos'è | Da dove | Nome in `misure.json` |
|---|---|---|
| lato nord | `museionline.info` | mus |
| lato nord, di fronte | `unpotpourri.it/2022/11/29/otranto-in-un-giorno/` | u4 |
| spigolo nord-ovest con la porta; pianta | `wwwbisanzioit.blogspot.com/2015/09/la-chiesa-di-san-pietro-otranto.html` | bfac |
| spigolo sud-ovest | blog di `salentome.com` | sme |
| spigolo sud-est con le absidi | `comune.otranto.le.it/novita/basilica-di-san-pietro/` | com |
| lato sud dalla scalinata; lato nord-est | `viaggiatricecuriosa.it` | cs |
| spigolo sud-ovest e lato sud (controllo) | `voyagesdecidela.com` | |
| campaniletto (dettaglio) | `discoverotranto.com/en/san-pietro-church/` | |
| tetti dall'alto, pianta | `millenaire1.fr/409_14_41_otrante.html` | |
| pianta, tetti | ortofoto 2016, 2019 e 2023, Carta Tecnica, Regione Puglia - SIT (dati pubblici) | |

## Misurato
- Sei foto da lati diversi risolte insieme (`misure.json`), scala dal quadrato visto nelle ortofoto: muri, frontoni, archi ciechi, finestre, porta, absidi, tamburo, campaniletto. Scarto di solito sotto i 4 punti dell'immagine.
- Conci, intonaci e rappezzi: letti sulle stesse foto raddrizzate col metro sopra.

## Stimato
- Tetti, gradoni delle absidi e finestrelle del tamburo: presi a occhio da una foto aerea piccola. Il pinnacolo in cima (fra 9,2 e 9,4 m dalla soglia secondo le foto da terra) ha forma ipotizzata, qui arriva a circa 9,1 m.
- La strada attorno è in pendenza (circa 1,3 m fra nord-ovest e sud-est): nel gioco il modello poggia in piano, 60 cm sotto la soglia, con tre gradini (nel vero due o tre).
- L'interno con gli affreschi non c'è.
