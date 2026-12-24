# Torre del Parco (Lecce): fonti

La torre tonda del 1419 col fossato, la terrazza sopra i due archi del viale e lo scalone del giardino. Ricetta: `Modelli/lecce_torre_parco.py`.

## Posizione
- Il punto del luogo sta fra la torre e la terrazza; `heading` 114,3. Nelle misure x corre lungo il lato ovest della terrazza (0 = spigolo verso la torre,
  positivo verso sud), z parte dalla strada, d dal filo della terrazza verso ovest. Coordinate del modello = misure − (16,49; 4,07).
- Il fossato è vero: `scavo` nel luogo (fondo a −4,30 m), quindi dopo averlo cambiato va rilanciato `Tools/genera_rilievo.py`. Lo stesso giro è scritto
  nella ricetta (`SCAVO`): vanno cambiati insieme.
- Due vie di OpenStreetMap passavano contro i pilastri degli archi: le sposta `Tools/correggi_vie.py` (`Tools/sorgenti/vie.json`), coi loro cartelli.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
Non sono a licenza libera: servono solo per prendere misure e colori, e non vanno copiate qui dentro.

| Nome in `misure.json` | Da dove viene |
|---|---|
| sud_est (`A.jpg`), ponte (`B.jpg`), dalla_terrazza (`C.jpg`), terrazza_da_sud (`D.jpg`) | https://www.icastelli.net/it/dimora-storica-torre-del-parco-1419 (foto 50993738, 50993745, 50993751, 50993734) |
| ovest_notte (`W.jpg`) | https://www.nomads-travel-guide.com/places/torre-del-parco/ |
| scala_ovest (`H.jpg`) | https://www.torredelparco.com/ (foto grande in cima alla pagina) |

Per il lato nord, solo guardato: un disegno del complesso sul sito della torre. È un'opera firmata: non va ricalcata né copiata.
Ortofoto della Regione Puglia - SIT Puglia; pianta © OpenStreetMap contributors (ODbL).

## Misurato
- Torre: raggio 8,9 m in basso e 8,26 in alto, 19,2 m dalla strada e 23,5 dal fondo del fossato, 26 merli, sporti, finestre, porta, pietra consumata.
- Ponte di legno, passaggio ad arco fra torre e terrazza, i due archi del viale (raggio 3,2 m), balaustra, urne.
- Pianta di torre, fossato e terrazza dall'ortofoto.
- Le macchine sono risolte insieme, con scarti di 1-9 pixel. Le due di ovest (`W` e `H`) possono sbagliare di 3-5 m lungo x, quindi lo scalone è meno sicuro.

## Stimato, da correggere se arrivano foto
- **Finestre a nord della torre**: posizioni a occhio dal disegno.
- **Scalone**: la prima rampa e il pianerottolo a 3,5 m si vedono; la seconda rampa fino a terra è di fantasia (nel vero il giardino a sud è più alto della strada).
- **Aquila imperiale del 1582** fra i due archi: figura semplificata.
- **Cancello davanti al ponte**, arredi della terrazza e siepi: di fantasia.

## Adattato al gioco
- Il pilastro d'ingresso a sud è 2 m più in là del vero, per non stare sulla carreggiata.
- L'inferriata verso Via Sardegna è 3,5 m più dentro, per lasciare il marciapiede.
- Le porte sono chiuse: l'interno non c'è. Si sale sulla terrazza, si passa fino alla porta della torre e si scende nel fossato.
