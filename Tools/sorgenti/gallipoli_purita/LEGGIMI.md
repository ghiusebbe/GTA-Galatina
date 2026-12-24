# Santa Maria della Purità (Gallipoli): fonti

Sulla Riviera della città vecchia, davanti alla spiaggia della Purità. Ricetta: `Modelli/gallipoli_purita.py`.

Costruita fra il 1662 e il 1665 per la confraternita dei Bastasi, gli scaricatori del porto. Fuori è semplice, dentro ha tele di Luca Giordano e di Liborio Riccio. Notizie da [Wikipedia](https://it.wikipedia.org/wiki/Chiesa_di_Santa_Maria_della_Purit%C3%A0_(Gallipoli)) e dal [Comune di Gallipoli](https://www.comune.gallipoli.le.it/vivere-il-comune/territorio/da-visitare/item/chiesa-di-santa-maria-della-purita).

## Posizione
- Il punto del luogo sta 8 m dietro la facciata, sull'asse; `heading` 80,6: la facciata guarda a ponente, verso la spiaggia.
- La pianta combacia con le ortofoto. La sagoma di OpenStreetMap era circa 80 cm più avanti e alta 8 m: la toglie la `clearArea`.

## Foto (solo riferimento: nessuna è nel progetto o sul modello)
| Nome in `misure.json` | File su Wikimedia Commons |
|---|---|
| fronte, alto | `Gallipoli - Chiesa di Santa Maria della Purità - 2023-09-28`, 00-34-14 001 e 00-35-20 001 |
| sinistra | stessa serie, 2023-09-24 19-03-35 001 |
| destra | `Gallipoli , Puglia - panoramio (2)` |
| dettagli delle maioliche | stessa serie, 2023-09-15 08-30-33, numeri 002-004 |

Autori: Giacomo Resta (fronte, alto), Acquario51 (sinistra), Tommasopaiano (maioliche), tutte CC BY-SA 4.0 (Wiki Loves Monuments 2023); Patrick N., CC BY-SA 3.0 (destra).
Ortofoto 2016-2023 della Regione Puglia - SIT Puglia.
Le quattro foto sono risolte insieme; la scala viene dalla larghezza della facciata (11,04 m). Scarto mediano 1-2 pixel.

## Misurato
- Facciata: porte, finestre, pannelli di maiolica (piastrelle da 20 cm), cornicione a 11,05 m, attico con volute e pinnacoli a 14,1 m, croce a 15 m.
- Fianchi della navata, che si stringe verso il fondo: paraste, nicchione ad arco, pluviale.
- Presbiterio rialzato (13,6 m) col finestrone a mezza luna sopra il tetto; campanile a vela dalla cornice alle campane.
- Portale del cortile, parapetto, croce di ferro della Passione col basamento, scalini, rampa.

## Stimato, da correggere se arrivano foto
- **Retro e lato nord del presbiterio**: il finestrone a nord è copiato da quello a sud.
- **Base del campanile**: sta dietro il tetto della casa accanto.
- **Cortile dietro il portale**: nel modello è coperto da un lastrico a 5 m.
- **Fianco nord**: il nicchione è copiato dalle misure di quello a sud.

## Semplificato
- I tre pannelli di maiolica (Madonna col Bambino, San Giuseppe, San Francesco d'Assisi) sono **ridisegnati** dallo script guardando le foto: stesse figure, posizioni e colori, meno particolari; le scritte non si leggono.
- Mancano fioriere, paletti, cartelli e la veranda del ristorante accanto.
- Le porte sono chiuse: l'interno non c'è.
