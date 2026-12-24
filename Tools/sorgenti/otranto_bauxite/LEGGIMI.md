# Cava di bauxite di Otranto — fonti

Ricetta: `Modelli/otranto_bauxite.py`. Le canne: `Tools/modelli/canneto.py`. L'acqua e il nuoto: `Assets/Salento/Scripts/World/Laghi.cs` (campo `lago` del luogo).

## Posizione
- Punto vero del laghetto: 40.132133, 18.501062. Fuori dai paesi la mappa del gioco è accorciata e quel punto cade dentro il cerchio di Otranto:
  la cava sta quindi più a sud, sul pianoro dentro la curva della strada di Punta Palascia (`GIOCO`), col mare dietro come nel vero. È a misura vera e non è girata.
- Nel gioco il pianoro è 30 m più alto del vero (`SU`): cambia la quota sul mare, non la forma della conca.
- Il punto del luogo è l'arrivo della sterrata, sull'orlo di ponente (`PUNTO`).
- La sterrata `st_bauxite` va tracciata **senza** il luogo in `world.json`: la sua `clearArea` conta come ostacolo e la strada girerebbe al largo.
  Si toglie il luogo, si lancia `genera_minimappa.py --solo-strade`, si rimette il luogo.
- Se cambia il rilievo lì attorno va rilanciata la ricetta con `-- arredi`: le quote dell'orlo le legge da `rilievo.bytes`.

## Dati
- `misure.json`: curve di livello, punti quotati e riva del lago dalla Carta Tecnica 1:5.000; canneto, alberi e colore del suolo (una lettera ogni 2 m:
  e erba, a alberi, r rossa, o ocra, c chiara) dalle ortofoto. Regione Puglia - SIT Puglia.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Vista | Da dove |
|---|---|
| dall'orlo di ponente, verso il mare | [Cava di bauxite est.jpg](https://commons.wikimedia.org/wiki/File:Cava_di_bauxite_est.jpg) |
| da nord, la parete a costoni | [Ex Cava Bauxite - panoramio.jpg](https://commons.wikimedia.org/wiki/File:Ex_Cava_Bauxite_-_panoramio.jpg) |
| le altre | [categoria Otranto bauxite mine](https://commons.wikimedia.org/wiki/Category:Otranto_bauxite_mine) |

## Misurato
- Forma della conca, riva, quota dell'acqua, sentieri, posto degli alberi e del canneto, dove la terra è rossa, ocra, bianca o erbosa.

## Stimato
- Profondità del lago e forma del fondo.
- I solchi della pioggia e i costoni della parete sud: stanno dove si vedono nelle foto, ma uno per uno sono inventati.
- Quanto sale l'ocra sulla parete, altezza degli alberi e delle canne.
