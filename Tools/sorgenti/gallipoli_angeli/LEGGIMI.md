# Santa Maria degli Angeli (Gallipoli): fonti

Oratorio della confraternita di Santa Maria degli Angeli, del 1663 (la data è sulla targhetta di maiolica accanto alla porta), sulla Riviera Nazario Sauro all'angolo con Via Angeli. Facciata bianca con due porte uguali, il grande pannello di maioliche in mezzo e il fastigio a volute in cima. Ricetta: `Modelli/gallipoli_angeli.py`; i rilievi sono in `Modelli/gallipoli_angeli_figure.py`, le maioliche in `Modelli/gallipoli_angeli_maiolica.py`.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 52. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), controllata sulla foto aerea e sulla Carta Tecnica (Regione Puglia - SIT Puglia).
- Il fianco su Via Angeli rientra di quasi due gradi andando indietro: è così anche nella foto, non è un errore della mappa.
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`) e gradini e cordolo lo seguono.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001751`, serie `puglia2020`: due foto, la facciata quasi di fronte e l'angolo con Via Angeli. I numeri delle macchine in `misure.json` sono per i file grandi dimezzati.
In più una panoramica a 360 gradi presa dal bastione di fronte (`gallipoli_vr_003`, scheda `w0001707`), a circa 25 m: è l'unica che mostra la cima intera.

## Misurato
- Le due foto sono risolte insieme: scarto medio 2,5 pixel sulla prima e 6,3 sulla seconda, su foto larghe 2.456 e 3.680. La scala viene dalla larghezza della facciata sulla mappa (9,5 m).
- Facciata: lesene, marcapiano, cornicione (10,2-10,5 m), porte con cornice e timpano, battenti a formelle, riquadro delle maioliche, i due ovali incavati, targhetta.
- Fastigio: profilo, volute, riquadri con le palmette, festone, edicola, dadi d'angolo col cherubino e il vaso a spicchi. Le due foto danno un profilo simmetrico entro pochi centimetri.
- Edicola e croce in cima: misurate mettendo insieme le due foto e la panoramica (fra loro discordano di circa 10 cm in altezza).
- Gradini, cordolo, primi due paletti; sul fianco lesene, finestroni murati, lampione, cavi e targa della via.

## Stimato, da correggere se arrivano altre foto
- **Retro, tetto e fianco sinistro**: il tetto si vede solo dall'alto (guaina rossa nell'ortofoto del 2019, chiara in quella del 2016); il resto è fatto come il fianco di Via Angeli.
- **Muro a sinistra e cortile**: il muro si vede di scorcio; nella realtà va avanti ancora un paio di metri, qui finisce dove la mappa ha la casa accanto. Dietro c'è solo il pavimento del cortile.
- **Terzo paletto** a destra: messo alla stessa distanza degli altri due.

## Semplificato o cambiato apposta
- Le maioliche sono ridipinte dallo script (Madonna, angioletti, isola di Sant'Andrea col faro, barche, scogliera): stessa composizione e stessi colori, disegno più semplice; le scritte piccole sono trattini.
- Gli angeli del fastigio sono rovinati anche nella realtà: restano panni e penne senza testa.
- La stella cometa di Natale sopra la porta del cortile non c'è: era temporanea.
- Il cordolo si ferma all'angolo per lasciare libero l'imbocco di Via Angeli.
- Le porte sono chiuse e l'interno non c'è.
