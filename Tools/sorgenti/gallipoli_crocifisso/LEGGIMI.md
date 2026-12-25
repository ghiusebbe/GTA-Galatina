# Oratorio del Santissimo Crocifisso (Gallipoli): fonti

Oratorio di confraternita sulla Riviera Nazario Sauro, subito a sinistra di San Domenico al Rosario. Facciata crema con le parti in rilievo arancio: due porte uguali, un pannello di maioliche in mezzo, in alto una nicchia tutta scolpita con una croce di tronchi e la scritta IN HOC SIGNO VINCES, cima a punta. A sinistra il corpo basso bianco della confraternita. Ricetta: `Modelli/gallipoli_crocifisso.py`; le sculture sono in `Modelli/gallipoli_crocifisso_figure.py`, le maioliche in `Modelli/gallipoli_crocifisso_maiolica.py`.

Data: il cartello davanti all'oratorio dice 1714, la scheda della Columbia 1750. Nel gioco si legge quella del cartello.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 51,9. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), controllata sulla foto aerea e sulla Carta Tecnica (Regione Puglia - SIT Puglia).
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`); marciapiede e cordolo lo seguono.

## Foto (solo guardate e misurate: diritti riservati, non sono nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001785`, serie `puglia2020`: una panoramica a 360 gradi presa dal bastione di fronte (`chiesadisandomenicoalrosario_vr_001`). In più una foto di San Domenico (scheda `w0001715`) dove l'oratorio si vede di tre quarti.

## Misurato
- La panoramica e la foto di tre quarti sono risolte insieme sfruttando la simmetria della facciata. La scala viene dalle piastrelle da 20 cm del pannello e torna con la pianta della mappa. Sovrapposti alla foto, i pezzi cadono entro 6-10 cm.
- Facciata intera: lesene, trabeazione con la fascia a scanalature, cornicione, ordine alto, fastigio (punta a 16,1 m dal marciapiede), le due porte con mensole e cornice, il pannello (2,0 x 2,4 m), la nicchia con urne, mascherone e frontone spezzato.
- Gradini e marciapiede a destra, dissuasore di pietra, cartello, faretti, lampione su Via Rosario, primo finestrone del fianco.

## Stimato, da correggere se arrivano altre foto
- **Fianco sul Vico Crocefisso e retro**: muri lisci; la forma viene dalla mappa e dalla foto aerea. Anche le finestrelle del corpo basso sul vicolo sono stimate.
- **Secondo finestrone di Via Rosario**: si vede solo in parte.
- **Tetto**: dall'alto è una copertura grigia a due falde basse; pendenza stimata.
- **Gradini e marciapiede a sinistra**: nelle foto li coprono le auto parcheggiate; sono lo specchio della destra, adattati alla strada.
- L'interno non c'è: le due porte sono chiuse.

## Semplificato o cambiato apposta
- Le sculture della nicchia sono rifatte a mano sui contorni delle foto, meno fitte del vero. Il viso del mascherone è scolpito da zero.
- Il pannello di maioliche è ridipinto dallo script in 256 pixel: la Madonna col Bambino, gli angioletti, i frati e la suora si riconoscono, ma le facce sono pochi tratti.
- Cavi e il quadro appoggiato fra le porte non ci sono.
