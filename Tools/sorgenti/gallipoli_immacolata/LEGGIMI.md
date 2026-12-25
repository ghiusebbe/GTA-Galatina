# Oratorio dell'Immacolata Concezione (Gallipoli): fonti

Oratorio di confraternita nel centro storico, in Via Raymondo Alessandro Pasca, accanto a San Francesco d'Assisi. Facciata ocra con le parti in rilievo azzurre: due porte uguali col timpano, un finestrone con la stella a sei punte, due lesene dai capitelli a foglie, il cornicione scrostato coperto di coppi, in cima un fastigio a volute con la croce di pietra fra due pinnacoli. A destra il muretto del cortile, davanti tre aiuole di piante grasse e i panettoni di cemento. Ricetta: `Modelli/gallipoli_immacolata.py`; capitelli, chiave, croce e piante sono in `Modelli/gallipoli_immacolata_figure.py`.

Data: 1767-1768 sul cartello davanti all'oratorio, 1768 nella scheda della Columbia. Nel gioco si legge quella del cartello.

## Posizione
- Il punto del luogo sta 5 m dietro la facciata; `heading` 164,5. Pianta da OpenStreetMap (© collaboratori di OpenStreetMap, ODbL), controllata sulla foto aerea e sulla Carta Tecnica (Regione Puglia - SIT Puglia): il contorno del modello cade sul tetto vero.
- L'isolato della mappa è diviso con `Tools/stacca_case.py gallipoli_immacolata`: sparisce solo il pezzo sotto l'oratorio.
- Il luogo ha `terrenoVero`: il terreno resta quello misurato del paese (`terreno.json`) e il lastricato lo segue.

## Foto (solo guardata e misurata: diritti riservati, non è nel progetto né sul modello)
Columbia University, Media Center for Art History, scheda `w0001707`, serie `puglia2020`: una panoramica a 360 gradi presa in mezzo alla strada, a 4,85 m dalla facciata (`gallipoli_vr_001`).

## Misurato
- La macchina della panoramica è ricostruita sulle coppie uguali della facciata (porte, timpani, basi, fasce); scala e verso vengono dalla carta del paese. C'è un punto di vista solo: le sporgenze vengono dalla sovrapposizione, non da due foto incrociate. Sovrapposti alla foto, i pezzi cadono quasi tutti entro 5-10 cm.
- Facciata intera: porte (vano 1,07 x 2,34 m), timpani, lesene, capitelli, trabeazione, finestrone, cornicione, fastigio, pinnacoli e croce.
- Le due lesene non stanno alla stessa distanza dall'asse delle porte, e la croce col finestrone cade 6 cm più a destra: è così nella foto.
- Muretto del cortile con porticina, cassetta e inferriata; aiuole, cartello, pluviale, telecamere.

## Stimato, da correggere se arrivano altre foto
- **Fianchi e retro**: muri lisci color intonaco; la forma viene dalla mappa e dalla foto aerea.
- **Tetto**: dall'alto è una copertura grigia; pendenza stimata.
- **Muro fra le porte e il finestrone**: nella foto lo copre un pannello provvisorio per l'Anno Giubilare 2019-2020, che non è stato messo.
- **Interno del cortile**: non si vede. Porte dell'oratorio e porticina sono chiuse.

## Semplificato o cambiato apposta
- I panettoni di cemento stanno più vicini alla facciata del vero (circa un metro): così restano sul bordo della strada del gioco e non in mezzo.
- Capitelli, chiave e croce sono scolpiti a mano sui contorni della foto, meno fitti del vero.
- Le chiazze dove la tinta è caduta stanno nelle zone giuste, ma la loro forma è disegnata dallo script.
- Cavi e auto parcheggiate non ci sono.
