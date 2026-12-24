# Castello Pio (Casarano): fonti

Villa neogotica in forma di castello su Corso Venti Settembre, dentro un giardino murato: facciata merlata con quattro bifore, loggia in cima a una scalinata a due rampe, torre con quattro archi e balcone traforato, due torri basse dietro coi portici da cui passavano le carrozze. Oggi è una struttura riabilitativa: nel gioco è solo «Castello Pio». Ricetta: `Modelli/casarano_castello_pio.py`.

## Storia
- La fece costruire la famiglia Pio. Le pagine non vanno d'accordo sulla data: fra la fine dell'Ottocento e i primi del Novecento.
- Pagine lette: https://www.mondimedievali.it/castelli/casarano-castello-pio/ , http://castelliere.blogspot.com/2015/02/il-castello-di-lunedi-9-febbraio.html , https://www.sangiovannicasarano.it/il-restauro/ , https://www.hdsalento.com/en/casarano/

## Posizione e terreno
- Il punto del luogo sta 3 m dietro la facciata, sull'asse della loggia. `heading` 199,9: la facciata guarda a nord-nordest, verso il corso.
- Il terreno scende di quasi quattro metri dal cancello al cortile di dietro. Il luogo ha `terrenoVero`: il gioco non lo spiana e sono i pavimenti del modello a seguirlo, coi nodi di `terreno.json`.
  Dopo ogni `genera_rilievo.py`: `python3 Tools/terreno_modello.py casarano_castello_pio --controlla`.
- Il muro di cinta è quello vero della città; il varco del cancello lo apre `python3 Tools/natura_paesi.py casarano --solo-cancelli` (da rilanciare dopo `dettagli_citta.py casarano`). Pilastri e battenti sono nel modello.
- Pini, lecci e cespugli del giardino sono `arredi` in `world.json`: nella foto aerea il castello è in mezzo a un bosco, qui sono una ventina e messi a occhio.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)

| Nome | File delle misure | Che cosa | Da dove |
|---|---|---|---|
| h3 | `misure.json` | facciata intera a colori, la migliore | hdsalento.com |
| p2 | `misure.json` | facciata di sbieco | mondimedievali.it |
| p1 | `misure.json` | cartolina a colori di decenni fa, prima della statua | mondimedievali.it |
| d3, d4 | `misure_retro.json` | dietro: portico, balcone e rientro bianco | sangiovannicasarano.it |

Nel retro x cresce verso est e il punto 0 è il muro delle parti rientrate. Servite senza misure: il fianco ovest (p4), il fronte della torre ovest e il portico da dentro (stesse pagine). Licenze non dichiarate: guardate e basta, da non ripubblicare. Ortofoto e Carta Tecnica: Regione Puglia - SIT Puglia.

## Misurato
- Facciata sulle tre foto risolte insieme (scarto da 1 a 5 pixel): larga 25,4 m, merli a 11 m, torre a 15,8 m dal piazzale.
- Retro sulle due foto di dietro: balconi, porte, finestrine, rientro largo 3,3 m, torretta coi merli a coda di rondine (cima a 13,5 m), portici profondi 6,5 m con gli archi larghi 3,5.
- Torri di dietro: più basse di come sembrano nelle foto aeree, merli a 7,6 m; altezza dalla foto d3, posto dall'inclinazione dei tetti fra le ortofoto del 2016 e del 2019.

## Stimato, da correggere se arrivano foto
- **Fianco est e retro a est**: copiati dalla parte ovest. Nessuna foto.
- **Verande laterali**: tetto e lunghezza dalle foto aeree, finestre e altezza a occhio.
- **Loggia**: profonda 3 m, a occhio.
- **Cancello**: due ali di muro, pilastri e battenti da una foto aerea; altezza e disegno inventati.
- **Terreno dietro**: quello del gioco; dal vero il cortile può essere più basso di qualche decina di centimetri.
- **Statua**: figura generica in giacca, senza nome e senza somiglianza; la foto è troppo piccola per leggerne la dedica.
- **Non fatti**: la rampa per disabili a sinistra della scalinata, i condizionatori, i pannelli solari sul tetto.
