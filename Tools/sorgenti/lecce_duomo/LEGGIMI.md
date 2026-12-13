# Lecce, Piazza Duomo — fonti

Modello `lecce_duomo` (`Modelli/citta_salento.py`, funzione `lecce_duomo`). Tutto modellato, nessuna foto nel modello.

## Pianta
OpenStreetMap (© contributori OSM, ODbL), origine lat 40.35135, lon 18.16895:
Duomo di Lecce (way 299833831), Campanile del Duomo (way 231330891, `height=70`), Piazza Duomo (way 39704222),
Palazzo del Seminario (relazione 9969918, contorno way 718782933).
Episcopio e palazzi dell'ingresso non sono disegnati come edifici in OpenStreetMap: seguono il bordo della piazza,
con una profondità stimata (10 m e 9 m).

## Foto guardate (Wikimedia Commons, solo come riferimento)
Dalle categorie `Piazza Duomo (Lecce)`, `Duomo (Lecce)`, `Bell Tower of the cathedral (Lecce)`, `Episcopio (Lecce)`,
`Palazzo del Seminario (Lecce)`:
"Piazza Duomo (Lecce) 01.jpg", "Lecce cathedral with tower.jpg", "Puglia Lecce1 tango7174.jpg",
"Lecce, Duomo, facciata (1).jpg", "Duomo di Lecce - Campanile.jpg", "Episcopio Lecce.jpg",
"Palazzo del Seminario di Lecce.jpeg", "Lecce PALAZZI GEMELLI.jpg".
Autori e licenze non letti: vanno controllati sulle pagine dei file prima di citarli altrove.

## Dalle foto
- Facciata nord del Duomo: gradini, quattro colonne su piedistallo, portale ad arco, due nicchie con statue,
  trabeazione, balaustra con statue, edicola di Sant'Oronzo con colonne, volute e coronamento a urne.
- Campanile: cinque piani che si stringono, balaustre a ogni piano, monofore, lapidi, pinnacoli a piramide sugli
  ultimi piani, tamburo ottagonale col cupolino.
- Episcopio: pianterreno a bugne con porte ad arco, loggiato ad archi con balaustra, attico, edicola con tre
  nicchie, orologio e campaniletto.
- Seminario: bugnato con ordine gigante, due file di finestre, portale con balcone e trifora, balaustra, attico arretrato.
- Palazzi gemelli dell'ingresso: archi a bugne al pianterreno, finestre al primo piano, occhi nel parapetto;
  pilastri dei propilei con le statue.

## Plausibile o semplificato
- Facciata principale a ovest del Duomo: non avevo una foto di fronte, l'impianto (lesene, portale, nicchie,
  timpano, campaniletto a vela) è plausibile.
- Altezze dei corpi e dei piani stimate dalle foto (campanile 70 m da OpenStreetMap); numero di campate di Episcopio
  e palazzi ricavato dalla lunghezza dei lati.
- Statue generiche (anche Sant'Oronzo), lapidi senza testo, intagli resi con forme semplici, colonne lisce.
- Il Seminario è un blocco pieno: il cortile col pozzo non c'è. Niente interni.
- La casa d'angolo tra Seminario e ingresso e la casa bassa accanto al campanile sono volumi generici.

## Dettagli aggiunti dopo
Dalle foto: capitelli a foglie e rosette del fregio sulla facciata nord, conchiglie nelle nicchie, oculi sui muri
lisci ai lati, mensole e urne sui cornicioni del campanile, rosette agli angoli delle lapidi, lesene e volute alle
monofore, costoloni del cupolino, semicolonne del loggiato, bugne a raggiera e stemma (sagoma) del portale del
Seminario, mensole del cornicione, persiane verdi dei palazzi.
Plausibili: specchiature delle porte, lanterne di ferro, tacche dell'orologio, posizione dei quattro lampioni
(Street Lamp 01 di Poly Haven, CC0, vedi `Modelli/props_cc0/LEGGIMI.md`), figura in cima al cupolino.

## Lastricato
Dalle foto (grandangolo dall'ingresso verso l'Episcopio su Wikimedia Commons, e «2048x1056 Piazza Duomo Lecce.JPG»,
CC BY-SA 3.0): una sola guida di lastre chiare, larga circa 1,5 m, sull'asse dall'ingresso all'Episcopio; ai due
lati le lastre sono posate in corsi diagonali (circa 45 gradi) che cambiano verso sulla guida, con corsi interi un
po' più chiari o più scuri. Stimati: posizione esatta dell'asse (`LDU_GUIDA`), larghezza della guida, misura delle
lastre (corsi di 1 m). Non ho trovato una vista aerea: la griglia regolare di fasce della prima versione era
inventata ed è stata tolta.

## Muro tra la facciata nord e il campanile
Dalle foto («Lecce cathedral with tower.jpg», CC BY-SA 3.0, e «Lecce, Duomo, facciata (1).jpg», CC BY-SA 4.0): è un
muro liscio più basso della facciata (arriva circa alla balaustra), con poche finestrelle, e dietro un corpo più alto
arretrato con altre finestre. Stimati: altezza (11,5 m), arretramento (3 m), posto delle finestrelle. Plausibili:
grate, pluviale, porticina di servizio.

## Tetti
Solo il Duomo ha il tetto a falde di coppi (dalle foto). Per gli altri edifici non ho una vista aerea: ho messo i
terrazzi piani tipici del centro di Lecce, con parapetto, torrini delle scale e comignoli. Sono plausibili, non
rilevati. Il Seminario ha davvero un cortile interno col pozzo barocco: nel modello c'è, ma posto, misure, archi,
finestre e pozzo (solo sagoma) sono stimati.
